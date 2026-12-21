export type TeacherAction = {
  discussion: string;
  activity: string;
  counterexample: string;
};

export const teacherActions: Record<string, TeacherAction> = {
  impetus_force: {
    discussion: "After a push ends, what changes the motion of an object?",
    activity:
      "Give a low-friction cart a brief push. Compare its motion with a cart on a rougher surface.",
    counterexample:
      "A puck gliding on frictionless ice retains its velocity even after the hand loses contact.",
  },
  motion_implies_force: {
    discussion:
      "Can an object move at constant velocity while its net force is zero?",
    activity:
      "Draw force diagrams for a cart moving steadily while being pulled against friction.",
    counterexample:
      "An elevator traveling at steady speed has equal cable tension and weight.",
  },
  heavier_falls_faster: {
    discussion:
      "What happens to gravitational force and inertia when mass doubles?",
    activity:
      "Drop two similarly shaped objects of different masses together; discuss air resistance and compare their motion.",
    counterexample:
      "In a vacuum, two masses released together from equal heights arrive together.",
  },
  mass_implies_force: {
    discussion:
      "Why can two objects experience equal forces yet different accelerations?",
    activity:
      "Press two force sensors together, then compare accelerations of different-mass carts under equal forces.",
    counterexample:
      "Two skaters of unequal mass exert equal and opposite contact forces as they push apart.",
  },
  centrifugal_force: {
    discussion:
      "Which direction does velocity change while an object moves in a circle?",
    activity:
      "Trace the path of a toy rolling around a circular guide and predict its direction when the guide ends.",
    counterexample:
      "When the guide ends the toy initially moves tangent to the circle, rather than radially outward.",
  },
  velocity_acceleration_confusion: {
    discussion: "How can velocity be zero while acceleration is nonzero?",
    activity:
      "Sketch velocity versus time for a cart rolling up and back down an incline; compare the value and slope at the turning point.",
    counterexample:
      "At the top of a vertical toss, gravity still accelerates the object downward.",
  },
  obstacles_no_force: {
    discussion: "Can a stationary obstacle exert a contact force?",
    activity:
      "Press a spring scale against a fixed post and inspect its reading while everything remains stationary.",
    counterexample:
      "A rigid post balances an applied push with an equal and opposite contact force.",
  },
  only_active_agents_exert_force: {
    discussion: "How does a supporting surface respond when its load changes?",
    activity:
      "Place a book on a scale, then add a second book and compare the scale readings.",
    counterexample:
      "A stationary platform pushes upward more strongly when someone presses down on a crate resting on it.",
  },
};
